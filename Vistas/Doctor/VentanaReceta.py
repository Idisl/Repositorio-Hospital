import tkinter as tk
from tkinter import messagebox
from datetime import date
import os

from reportlab.pdfgen import canvas

from ConexionBD.conexion import get_db_connection


class VentanaReceta:

    def __init__(
            self,
            parent,
            id_doctor,
            datos_cita,
            callback_actualizar=None,
            callback_cerrar=None):

        self.window = tk.Toplevel(parent)

        self.id_doctor = id_doctor
        self.datos_cita = datos_cita

        self.callback_actualizar = callback_actualizar
        self.callback_cerrar = callback_cerrar

        self.window.title("Emitir Receta")
        self.window.geometry("700x700")

        tk.Label(
            self.window,
            text=f"Paciente: {datos_cita['nombre_paciente']}",
            font=("Arial", 12, "bold")
        ).pack(pady=10)

        tk.Label(
            self.window,
            text=f"Cita: {datos_cita['id_cita']}"
        ).pack()

        # Diagnóstico
        tk.Label(
            self.window,
            text="Diagnóstico"
        ).pack(anchor="w", padx=20)

        self.txt_diagnostico = tk.Text(
            self.window,
            height=4,
            width=80
        )
        self.txt_diagnostico.pack(
            padx=20,
            pady=5
        )

        # Tratamiento
        tk.Label(
            self.window,
            text="Tratamiento"
        ).pack(anchor="w", padx=20)

        self.txt_tratamiento = tk.Text(
            self.window,
            height=4,
            width=80
        )
        self.txt_tratamiento.pack(
            padx=20,
            pady=5
        )

        # Medicamentos
        tk.Label(
            self.window,
            text="Medicamentos"
        ).pack(anchor="w", padx=20)

        self.txt_medicamentos = tk.Text(
            self.window,
            height=4,
            width=80
        )
        self.txt_medicamentos.pack(
            padx=20,
            pady=5
        )

        # Observaciones
        tk.Label(
            self.window,
            text="Observaciones"
        ).pack(anchor="w", padx=20)

        self.txt_observaciones = tk.Text(
            self.window,
            height=4,
            width=80
        )
        self.txt_observaciones.pack(
            padx=20,
            pady=5
        )

        # BOTÓN GUARDAR
        tk.Button(
            self.window,
            text="GUARDAR RECETA",
            bg="green",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.guardar_receta
        ).pack(
            pady=10
        )

        # BOTÓN PDF

    def guardar_receta(self):

        diagnostico = self.txt_diagnostico.get(
            "1.0",
            tk.END
        ).strip()

        tratamiento = self.txt_tratamiento.get(
            "1.0",
            tk.END
        ).strip()

        medicamentos = self.txt_medicamentos.get(
            "1.0",
            tk.END
        ).strip()

        observaciones = self.txt_observaciones.get(
            "1.0",
            tk.END
        ).strip()

        if not diagnostico:
            messagebox.showwarning(
                "Aviso",
                "Debe capturar el diagnóstico."
            )
            return

        conn = get_db_connection()

        try:

            cursor = conn.cursor()

            # ==========================================
            # INSERTAR RECETA
            # ==========================================

            cursor.execute("""
                           INSERT INTO Receta
                           (Id_Cita,
                            Fecha,
                            Diagnostico,
                            Tratamiento,
                            Medicamentos,
                            Observaciones)
                               OUTPUT INSERTED.Id_Receta
                           VALUES
                               (?, ?, ?, ?, ?, ?)
                           """,
                           (
                               self.datos_cita['id_cita'],
                               date.today(),
                               diagnostico,
                               tratamiento,
                               medicamentos,
                               observaciones
                           ))

            resultado = cursor.fetchone()

            if not resultado:
                raise Exception(
                    "No se pudo obtener el Id_Receta generado."
                )

            id_receta = resultado[0]

            # ==========================================
            # DATOS DE LA CITA
            # ==========================================

            cursor.execute("""
                           SELECT Id_Paciente,
                                  Id_Doctor,
                                  Fecha_Cita,
                                  Hora_Inicio
                           FROM Citas
                           WHERE Id_Cita = ?
                           """,
                           (self.datos_cita['id_cita'],))

            cita = cursor.fetchone()

            if not cita:
                raise Exception(
                    "No se encontró la cita seleccionada."
                )

            id_paciente = cita[0]
            id_doctor = cita[1]
            fecha_cita = cita[2]
            hora_cita = cita[3]

            # ==========================================
            # CAMBIAR ESTATUS A ATENDIDA
            # ==========================================

            cursor.execute("""
                           UPDATE Citas
                           SET Id_Estatus = 2
                           WHERE Id_Cita = ?
                           """,
                           (self.datos_cita['id_cita'],))

            # ==========================================
            # BUSCAR HISTORIAL
            # ==========================================

            cursor.execute("""
                           SELECT TOP 1 Id_Historial
                           FROM HistorialPaciente
                           WHERE Id_Paciente = ?
                           """,
                           (id_paciente,))

            historial = cursor.fetchone()

            if historial:
                id_historial = historial[0]
            else:
                raise Exception(
                    f"No existe historial para el paciente {id_paciente}"
                )

            # ==========================================
            # BUSCAR USUARIO DEL DOCTOR
            # ==========================================

            cursor.execute("""
                           SELECT TOP 1 U.Id_Usuario
                           FROM Doctores D
                                    INNER JOIN Empleados E
                                               ON D.Id_Empleado = E.Id_Empleado
                                    INNER JOIN Usuario U
                                               ON E.Id_Usuario = U.Id_Usuario
                           WHERE D.Id_Doctor = ?
                           """,
                           (id_doctor,))

            usuario = cursor.fetchone()

            if usuario:
                id_usuario = usuario[0]
            else:
                raise Exception(
                    f"No existe usuario asociado al doctor {id_doctor}"
                )

            # ==========================================
            # INSERTAR BITÁCORA
            # ==========================================

            cursor.execute("""
                           INSERT INTO BitacoraHistorialCitas
                           (Id_Historial,
                            Id_Cita,
                            Id_Paciente,
                            Id_Doctor,
                            Id_Receta,
                            Id_Usuario,
                            Maquina_IP,
                            Estatus_Consulta,
                            Fecha_Movimiento,
                            Fecha_Cita,
                            Hora_Cita)
                           VALUES (?, ?, ?, ?, ?, ?,
                                   ?, ?,
                                   GETDATE(),
                                   ?, ?)
                           """,
                           (
                               id_historial,
                               self.datos_cita['id_cita'],
                               id_paciente,
                               id_doctor,
                               id_receta,
                               id_usuario,
                               "127.0.0.1",
                               "ATENDIDA",
                               fecha_cita,
                               hora_cita
                           ))

            conn.commit()

            # ==========================================
            # PDF
            # ==========================================

            self.generar_pdf(
                diagnostico,
                tratamiento,
                medicamentos,
                observaciones
            )

            messagebox.showinfo(
                "Éxito",
                "Receta guardada correctamente."
            )

            if self.callback_actualizar:
                self.callback_actualizar()

            self.window.destroy()

            if self.callback_cerrar:
                self.callback_cerrar()

        except Exception as e:

            conn.rollback()

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            conn.close()

    def generar_pdf_desde_formulario(self):

        diagnostico = self.txt_diagnostico.get(
            "1.0",
            tk.END
        ).strip()

        tratamiento = self.txt_tratamiento.get(
            "1.0",
            tk.END
        ).strip()

        medicamentos = self.txt_medicamentos.get(
            "1.0",
            tk.END
        ).strip()

        observaciones = self.txt_observaciones.get(
            "1.0",
            tk.END
        ).strip()

        self.generar_pdf(
            diagnostico,
            tratamiento,
            medicamentos,
            observaciones
        )

        messagebox.showinfo(
            "PDF",
            "PDF generado correctamente."
        )

    def generar_pdf(
            self,
            diagnostico,
            tratamiento,
            medicamentos,
            observaciones):

        nombre_pdf = f"Receta_{self.datos_cita['id_cita']}.pdf"

        pdf = canvas.Canvas(nombre_pdf)

        ancho, alto = pdf._pagesize

        y = alto - 50

        # Título
        pdf.setFont("Helvetica-Bold", 20)
        pdf.drawCentredString(
            ancho / 2,
            y,
            "RECETA MÉDICA"
        )

        y -= 60

        # Datos generales
        pdf.setFont("Helvetica", 12)

        pdf.drawString(
            50,
            y,
            f"Paciente: {self.datos_cita['nombre_paciente']}"
        )

        y -= 25

        pdf.drawString(
            50,
            y,
            f"Cita: {self.datos_cita['id_cita']}"
        )

        y -= 25

        pdf.drawString(
            50,
            y,
            f"Fecha: {date.today()}"
        )

        y -= 50

        # Función auxiliar para imprimir bloques
        def escribir_bloque(titulo, texto, y_actual):

            pdf.setFont("Helvetica-Bold", 14)
            pdf.drawString(50, y_actual, titulo)

            y_actual -= 30

            pdf.setFont("Helvetica", 12)

            # Respeta saltos de línea
            for linea in texto.splitlines():

                if not linea.strip():
                    y_actual -= 15
                    continue

                pdf.drawString(
                    70,
                    y_actual,
                    linea
                )

                y_actual -= 20

            return y_actual - 20

        # Diagnóstico
        y = escribir_bloque(
            "Diagnóstico:",
            diagnostico,
            y
        )

        # Tratamiento
        y = escribir_bloque(
            "Tratamiento:",
            tratamiento,
            y
        )

        # Medicamentos
        y = escribir_bloque(
            "Medicamentos:",
            medicamentos,
            y
        )

        # Observaciones
        y = escribir_bloque(
            "Observaciones:",
            observaciones,
            y
        )

        # Firma
        y -= 50

        pdf.line(
            50,
            y,
            250,
            y
        )

        pdf.drawString(
            90,
            y - 20,
            "Firma del Médico"
        )

        pdf.save()

        messagebox.showinfo(
            "PDF Generado",
            f"Se generó correctamente:\n{nombre_pdf}"
        )
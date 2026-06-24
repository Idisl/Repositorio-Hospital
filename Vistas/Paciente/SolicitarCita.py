import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date, timedelta, datetime, time

from ConexionBD.conexion import get_db_connection

import random
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

from PIL import Image, ImageTk


#---------------------------------------------------
#COMPROBANTE

def generar_linea_pago_pdf(folio_cita, paciente, costo_float, ruta_guardado):
    referencia = random.randint(1000000000, 9999999999)

    c = canvas.Canvas(ruta_guardado, pagesize=letter)
    ancho, alto = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(ancho / 2, alto - 50, "LÍNEA DE PAGO - COMPROBANTE DE CITA")

    c.setFont("Helvetica", 12)
    c.drawString(50, alto - 100, f"Folio de cita: {folio_cita}")
    c.drawString(50, alto - 120, f"Paciente: {paciente}")
    c.drawString(50, alto - 140, f"Monto a pagar: ${costo_float:.2f}")
    c.drawString(50, alto - 160, f"Número de referencia: {referencia}")

    c.save()
    return ruta_guardado

#----------------------------------------------


def verificar_cita_proxima(id_paciente, id_doctor):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dbo.fn_PacienteTieneCitaActiva(?,?)
        """, (id_paciente, id_doctor))

        conteo = cursor.fetchone()[0]

        return conteo == 0

    except Exception as e:
        print("Error verificar cita próxima:", e)
        return False

    finally:
        if conn:
            conn.close()


def verificar_conflicto_cita(id_doctor, fecha_cita, hora_inicio):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dbo.fn_DoctorTieneConflicto(?, ?, ?)
        """, (id_doctor, fecha_cita, hora_inicio))

        conteo = cursor.fetchone()[0]

        return conteo == 0
        #True si no hay conlico osea si conteo = 0
        #False si hay conlico osea si conteo = 1

    except Exception as e:
        print("Error verificar conflicto cita:", e)
        return False

    finally:
        if conn:
            conn.close()


def verificar_estatus_doctor(id_doctor):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""SELECT dbo.fn_DoctorActivo(?)
        """, (id_doctor))

       # cursor.execute("""
        #    SELECT E.Estatus
         #   FROM Doctores D
          #  INNER JOIN Empleados E
           #     ON D.Id_Empleado = E.Id_Empleado
            #WHERE D.Id_Doctor = ?
        #""", (id_doctor,))

        resultado = cursor.fetchone()

        if resultado and resultado[0] == 1:
            return True

        return False

    except Exception as e:
        print("Error verificar estatus doctor:", e)
        return False

    finally:
        if conn:
            conn.close()


class SolicitarCitaPaciente:
    def __init__(self, parent, id_usuario_logueado, callback):
        self.window = tk.Toplevel(parent)
        self.window.title("Nueva Cita Médica")
        self.window.geometry("600x650")
        self.window.configure(bg="#000000")
        self.window.grab_set()

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        ruta_hospital = os.path.join(
            os.path.dirname(__file__),
            "hospital.png"
        )

        self.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.window.iconphoto(False, self.logo_imagen)

        self.imagen2 = tk.PhotoImage(file=ruta_hospital)
        #self.window.iconphoto(False, self.imagen2)

        self.id_usuario = id_usuario_logueado
        self.callback = callback

        self.id_paciente = None
        self.especialidades_data = {}
        self.doctores_data = {}
        self.doctores_consultorio = {}
        self.id_consultorio_actual = None

        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        self.identificar_paciente()
        self.principal()
        self.cargar_especialidades()
        #self.cargar_consultorios()

    def identificar_paciente(self):
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT Id_Paciente
                FROM Paciente
                WHERE Id_Usuario = ?
            """, (self.id_usuario,))

            row = cursor.fetchone()

            if row:
                self.id_paciente = row[0]
            else:
                messagebox.showerror("Error", "Debe completar su alta de paciente primero.")
                self.window.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo identificar al paciente:\n{str(e)}")

        finally:
            if conn:
                conn.close()

    def principal(self):
        self.main_frame = tk.Frame(self.window, bg="white", padx=40, pady=20, relief= "groove", bd= 20)
        self.main_frame.pack(expand=True, fill='both')

        tk.Label(
            self.main_frame,
            text="AGENDAR CITA MÉDICA",
            font=("Arial", 18, "bold"),
            fg="black",
            bg="white",
            #relief = "groove"
        ).pack(pady=(0, 20))

        tk.Label(self.main_frame, text="Especialidad:", fg="black", bg="white").pack(anchor="w")
        self.cb_esp = ttk.Combobox(self.main_frame, state="readonly", font=("Arial", 10))
        self.cb_esp.pack(fill="x", pady=5)
        self.cb_esp.bind("<<ComboboxSelected>>", self.actualizar_doctores)

        tk.Label(self.main_frame, text="Doctor:", fg="black", bg="white").pack(anchor="w")
        self.cb_doc = ttk.Combobox(self.main_frame, state="readonly", font=("Arial", 10))
        self.cb_doc.pack(fill="x", pady=5)
        self.cb_doc.bind("<<ComboboxSelected>>", self.filtrar_horas_disponibles)

        self.lbl_consultorio = tk.Label(
            self.main_frame,
            text="Consultorio: seleccione un doctor",
            fg="black",
            bg="white"
        )
        self.lbl_consultorio.pack(anchor="w", pady=5)

        self.txt_consultorio = ttk.Entry(
            self.main_frame,
            font=("Arial", 10),
            state="readonly"
        )
        self.txt_consultorio.pack(fill="x", pady=5)

        tk.Label(self.main_frame, text="Fecha:", fg="black", bg="white").pack(anchor="w")

        min_d = date.today() + timedelta(days=2)
        max_d = date.today() + timedelta(days=90)

        self.de_fecha = DateEntry(
            self.main_frame,
            mindate=min_d,
            maxdate=max_d,
            date_pattern="yyyy-mm-dd",
            state="readonly"
        )
        self.de_fecha.pack(fill="x", pady=5)
        self.de_fecha.bind("<<DateEntrySelected>>", self.filtrar_horas_disponibles)

        tk.Label(self.main_frame, text="Horarios disponibles:", fg="black", bg="white").pack(anchor="w")
        self.cb_hora = ttk.Combobox(self.main_frame, state="readonly", font=("Arial", 10))
        self.cb_hora.pack(fill="x", pady=5)

        self.btn_guardar = tk.Button(
            self.main_frame,
            text="CONFIRMAR CITA",
            font=("Arial", 11, "bold"),
            bg="#91d7ae",
            fg="black",
            pady=12,
            command=self.validar_y_guardar
        )
        self.btn_guardar.pack(fill="x", pady=30)

        ruta = os.path.join(os.path.dirname((__file__)),"hospital.png")
        img = Image.open(ruta)
        img = img.resize((150, 150))

        self.imagen2 = ImageTk.PhotoImage(img)

        self.imagen = tk.Label(
            self.main_frame,
            image = self.imagen2,
            bg = "white"
        )

        self.imagen.pack( pady=10)

    def cargar_especialidades(self):
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT Id_Especialidad, Nombre
                FROM Especialidades
                WHERE Estado = 'Activo' OR Estado IS NULL
            """)

            self.especialidades_data = {
                nombre: id_especialidad
                for id_especialidad, nombre in cursor.fetchall()
            }

            self.cb_esp["values"] = list(self.especialidades_data.keys())

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar especialidades:\n{str(e)}")

        finally:
            if conn:
                conn.close()

 #   def cargar_consultorios(self):
  #      conn = None
#
 #       try:
  #          conn = get_db_connection()
   #         cursor = conn.cursor()
#
 #              SELECT Id_Consultorio, Edificio, Piso, Numero
  #              FROM Consultorio
   #         """)
#
 #           self.consultorios_data = {}

  #          for id_consultorio, edificio, piso, numero in cursor.fetchall():
   #             texto = f"{id_consultorio} - Edificio {edificio}, Piso {piso}, Consultorio {numero}"
    #            self.consultorios_data[texto] = id_consultorio

     #       self.cb_consultorio["values"] = list(self.consultorios_data.keys())

      #      if self.consultorios_data:
      #          self.cb_consultorio.current(0)

       # except Exception as e:
        #    messagebox.showerror("Error", f"No se pudieron cargar consultorios:\n{str(e)}")

     #   finally:
      #      if conn:
       #         conn.close()

    def actualizar_doctores(self, event=None):
        id_esp = self.especialidades_data.get(self.cb_esp.get())

        if not id_esp:
            return

        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 
                    D.Id_Doctor,
                    E.Nombre + ' ' + E.Apellido_Pat +
                    CASE
                        WHEN E.Apellido_Mat IS NULL THEN ''
                        ELSE ' ' + E.Apellido_Mat
                    END AS Nombwhiteoctor,
                    D.Id_Consultorio
                FROM Doctores D
                INNER JOIN Empleados E
                    ON D.Id_Empleado = E.Id_Empleado
                WHERE D.Id_Especialidad = ?
                    AND E.Estatus = 'Activo'
            """, (id_esp,))

            self.doctores_data = {}
            self.doctores_consultorio = {}

            for id_doctor, nombre_doctor, id_consultorio in cursor.fetchall():
                self.doctores_data[nombre_doctor] = id_doctor
                self.doctores_consultorio[nombre_doctor] = id_consultorio

            doctores_lista = list(self.doctores_data.keys())
            self.cb_doc["values"] = doctores_lista

            if doctores_lista:
                self.cb_doc.current(0)
            else:
                self.cb_doc.set("")

            self.filtrar_horas_disponibles()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar doctores:\n{str(e)}")

        finally:
            if conn:
                conn.close()

    def mostrar_consultorio(self):
        texto = "Consultorio no asignado"

        if self.id_consultorio_actual:
            conn = None
            try:
                conn = get_db_connection()
                cursor = conn.cursor()

                cursor.execute("""
                               SELECT Edificio, Piso, Numero
                               FROM Consultorio
                               WHERE Id_Consultorio = ?
                               """, (self.id_consultorio_actual,))

                row = cursor.fetchone()

                if row:
                    edificio, piso, numero = row
                    texto = f"Edificio {edificio}, Piso {piso}, Consultorio {numero}"

            except Exception:
                texto = "Error al cargar consultorio"

            finally:
                if conn:
                    conn.close()

        self.txt_consultorio.config(state="normal")
        self.txt_consultorio.delete(0, tk.END)
        self.txt_consultorio.insert(0, texto)
        self.txt_consultorio.config(state="readonly")

    def filtrar_horas_disponibles(self, event=None):
        id_doc = self.doctores_data.get(self.cb_doc.get())

        nombre_doc = self.cb_doc.get()
        self.id_consultorio_actual = self.doctores_consultorio.get(nombre_doc)
        self.mostrar_consultorio()

        if not id_doc:
            self.cb_hora["values"] = []
            self.cb_hora.set("")
            return

        fecha_sel = self.de_fecha.get_date()
        dia_semana = fecha_sel.weekday() + 1


        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

           # cursor.execute("""
            #    SELECT H.Hora_Entrada, H.Hora_Salida
             #   FROM Doctores D
              #  INNER JOIN Empleados E
               #     ON D.Id_Empleado = E.Id_Empleado
               # INNER JOIN Empleado_Horario EH
             #       ON E.Id_Empleado = EH.Id_Empleado
             #   INNER JOIN Horario H
             #      ON EH.Id_Horario = H.Id_Horario
             #   WHERE D.Id_Doctor = ?
             #     AND H.Dia_Semana = ?
             #     AND EH.Fecha_Inicio <= ?
              #    AND (EH.Fecha_Fin IS NULL OR EH.Fecha_Fin >= ?)
            #""", (id_doc, str(dia_semana), fecha_sel, fecha_sel))

            #horario = cursor.fetchone()

            #if not horario:
             #   self.cb_hora["values"] = ["Sin horario asignado"]
              #  self.cb_hora.current(0)
              #  return

            #hora_entrada, hora_salida = horario

            hora_entrada = time(9, 0)
            hora_salida = time(17, 0)

            cursor.execute("""
                SELECT CONVERT(CHAR(8), Hora_Inicio, 108)
                FROM Citas C
                INNER JOIN Estatus_Cita E
                    ON C.Id_Estatus = E.Id_Estatus
                WHERE C.Id_Doctor = ?
                  AND C.Fecha_Cita = ?
                  AND E.Nombre IN ('Agendada', 'Pagada', 'Pendiente')
            """, (id_doc, fecha_sel))

            ocupadas = [row[0] for row in cursor.fetchall()]

            disponibles = []

            for h in range(0, 24):
                hora_actual = time(h, 0)
                hora_str = f"{h:02d}:00:00"

                if hora_entrada <= hora_actual < hora_salida:
                    if hora_str not in ocupadas:
                        disponibles.append(hora_str)

            self.cb_hora["values"] = disponibles if disponibles else ["Sin disponibilidad"]

            if disponibles:
                self.cb_hora.current(0)
            else:
                self.cb_hora.set("Sin disponibilidad")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron filtrar horarios:\n{str(e)}")

        finally:
            if conn:
                conn.close()

    def obtener_id_estatus_agendada(self, cursor):
        cursor.execute("""
            SELECT Id_Estatus
            FROM Estatus_Cita
            WHERE Nombre = 'Agendada'
        """)

        row = cursor.fetchone()

        if row:
            return row[0]

        return 1

    def validar_y_guardar(self):
        id_doc = self.doctores_data.get(self.cb_doc.get())
        id_consultorio = self.id_consultorio_actual
        hora_sel = self.cb_hora.get()

        if not id_doc:
            messagebox.showwarning("Atención", "Seleccione un doctor.")
            return

        if not id_consultorio:
            messagebox.showwarning("Atención", "El doctor no tiene consultorio asignado.")
            return

        if not hora_sel or hora_sel in ["Sin disponibilidad", "Sin horario asignado"]:
            messagebox.showwarning("Atención", "Seleccione un horario válido.")
            return

        fecha_cita = self.de_fecha.get_date()
        hora_inicio = datetime.strptime(hora_sel, "%H:%M:%S").time()
        hora_fin = (datetime.combine(fecha_cita, hora_inicio) + timedelta(hours=1)).time()

        if not verificar_cita_proxima(self.id_paciente, id_doc):
            messagebox.showerror("Error", "Ya tiene una cita activa con este médico.")
            return

        #es equivalente a if () == False
        if not verificar_conflicto_cita(id_doc, fecha_cita, hora_inicio):
            messagebox.showerror("Error", "El médico ya tiene una cita en ese horario.")
            return

        if not verificar_estatus_doctor(id_doc):
            messagebox.showerror("Error", "El doctor seleccionado no está activo.")
            return

        self.finalizar_registro(id_doc, id_consultorio, fecha_cita, hora_inicio, hora_fin)

    def finalizar_registro(self, id_doc, id_consultorio, fecha_cita, hora_inicio, hora_fin):
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            id_estatus = self.obtener_id_estatus_agendada(cursor)

            cursor.execute("""
                INSERT INTO Citas
                (Id_Consultorio, Id_Doctor, Id_Paciente, Id_Estatus,
                 Fecha_Solicitud, Fecha_Cita, Hora_Inicio, Hora_Fin)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                id_consultorio,
                id_doc,
                self.id_paciente,
                id_estatus,
                datetime.now(),
                fecha_cita,
                hora_inicio,
                hora_fin
            ))

            cursor.execute("""
                SELECT TOP 1 Id_Cita
                FROM Citas
                WHERE Id_Paciente = ?
                  AND Id_Doctor = ?
                  AND Fecha_Cita = ?
                  AND Hora_Inicio = ?
                ORDER BY Id_Cita DESC
            """, (
                self.id_paciente,
                id_doc,
                fecha_cita,
                hora_inicio
            ))

            row = cursor.fetchone()

            if not row:
                raise Exception("No se pudo recuperar el folio de la cita.")

            folio = row[0]

            conn.commit()

            cursor.execute("""
                SELECT 
                    P.Nombre + ' ' + P.Apellido_Pat AS Paciente,
                    ES.Nombre AS Especialidad,
                    ES.Costo,
                    E.Nombre + ' ' + E.Apellido_Pat AS Doctor,
                    CO.Edificio,
                    CO.Piso,
                    CO.Numero
                FROM Citas C
                INNER JOIN Paciente P ON C.Id_Paciente = P.Id_Paciente
                INNER JOIN Doctores D ON C.Id_Doctor = D.Id_Doctor
                INNER JOIN Empleados E ON D.Id_Empleado = E.Id_Empleado
                INNER JOIN Especialidades ES ON D.Id_Especialidad = ES.Id_Especialidad
                INNER JOIN Consultorio CO ON C.Id_Consultorio = CO.Id_Consultorio
                WHERE C.Id_Cita = ?
            """, (folio,))

            datos = cursor.fetchone()

            if datos:
                paciente, especialidad, costo, doctor, edificio, piso, numero = datos

                carpeta_descargas = os.path.join(os.path.expanduser("~"), "Downloads")
                ruta_pdf = os.path.join(carpeta_descargas, f"comprobante_cita_{folio}.pdf")
                generar_linea_pago_pdf(folio, paciente, float(costo), ruta_pdf)

                comprobante = (
                    "COMPROBANTE DE CITA\n\n"
                    f"Folio cita: {folio}\n"
                    f"Paciente: {paciente}\n"
                    f"Fecha: {fecha_cita}\n"
                    f"Horario: {hora_inicio.strftime('%H:%M')} - {hora_fin.strftime('%H:%M')}\n"
                    f"Consultorio: Edificio {edificio}, Piso {piso}, Consultorio {numero}\n"
                    f"Especialidad: {especialidad}\n"
                    f"Doctor: {doctor}\n"
                    f"Costo: ${float(costo):.2f}\n"
                    f"Comprobante PDF: {ruta_pdf}\n\n"
                    "Tiene 8 horas para confirmar su pago.\n\n"
                    "Política de cancelación:\n"
                    "48 hrs de anticipación: devolución del 100%\n"
                    "24 hrs de anticipación: devolución del 50%\n"
                    "Menos de 24 hrs: devolución del 0%"
                )

                messagebox.showinfo("Cita registrada", comprobante)

            self.window.destroy()
            self.callback()

        except Exception as e:
            if conn:
                conn.rollback()

            messagebox.showerror("Error", f"No se pudo registrar la cita:\n{str(e)}")

        finally:
            if conn:
                conn.close()

    def finalizar(self):
        self.window.destroy()
        if self.callback:
            self.callback()


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()

    app = SolicitarCitaPaciente(root, 47, root.destroy)

    root.mainloop()
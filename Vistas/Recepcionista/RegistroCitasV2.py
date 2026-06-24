import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
import pyodbc
import re
from datetime import datetime, time, timedelta, date
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from ConexionBD.conexion import get_db_connection
from Vistas.Recepcionista.MenuPrincipal import *
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import random

# VARIABLES GLOBALES PARA ALMACENAR IDs
especialiadades_data = {}  # {Nombre: Id_Especialidad}
doctores_data = {}  # {Nombre Completo: Id_Doctor}

# VARIABLES DE TKINTER
root = None
combo_especialidad = None
combo_doctor = None
entry_paciente_id = None
date_entry_cita = None
combo_hora = None


def generar_linea_pago_pdf(folio_cita, paciente, costo, ruta_guardado):
    """
    Genera un PDF con la línea de pago de la cita.
    """
    referencia = random.randint(1000000000, 9999999999)

    c = canvas.Canvas(ruta_guardado, pagesize=letter)
    ancho, alto = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(ancho / 2, alto - 50, "LÍNEA DE PAGO - COMPROBANTE DE CITA")

    c.setFont("Helvetica", 12)
    c.drawString(50, alto - 100, f"Folio de cita: {folio_cita}")
    c.drawString(50, alto - 120, f"Paciente: {paciente}")
    c.drawString(50, alto - 140, f"Monto a pagar: ${costo:.2f}")
    c.drawString(50, alto - 160, f"Número de referencia: {referencia}")

    c.drawString(50, alto - 200, "Por favor use esta referencia para realizar su pago en línea o en sucursal.")
    c.save()

    return ruta_guardado


def obtener_paciente_por_id(id_paciente):
    """Verifica que el Id_Paciente exista y regresa su nombre completo."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            query = """
            SELECT Id_Paciente, Nombre, Apellido_Pat, Apellido_Mat
            FROM Paciente
            WHERE Id_Paciente = ?
            """
            cursor.execute(query, id_paciente)
            row = cursor.fetchone()
            if row:
                nombre_completo = f"{row[1]} {row[2]} {row[3] if row[3] else ''}".strip()
                return row[0], nombre_completo
            return None, None
        except Exception as e:
            print(f"Error al buscar paciente por Id: {e}")
            return None, None
        finally:
            conn.close()
    return None, None


# ---------------------------------------------------------------------------------
# WRAPPERS DE FUNCIONES ESCALARES DEFINIDAS EN LA BASE DE DATOS (dbo.fn_...)
# Estas reemplazan a los módulos FuncionesSQL/*.py: en vez de programar la
# lógica en Python, simplemente se invoca la función SQL con SELECT.
# ---------------------------------------------------------------------------------

def doctor_esta_activo(id_doctor: int) -> bool:
    """Llama a dbo.fn_DoctorActivo. Regresa True si el doctor está activo."""
    conn = get_db_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT dbo.fn_DoctorActivo(?)", id_doctor)
        row = cursor.fetchone()
        return bool(row[0]) if row else False
    except Exception as e:
        print(f"Error al validar estatus del doctor: {e}")
        return False
    finally:
        conn.close()


def doctor_tiene_conflicto(id_doctor: int, fecha_cita: date, hora_inicio: time) -> bool:
    """
    Llama a dbo.fn_DoctorTieneConflicto.
    Regresa True si el doctor YA tiene una cita en esa fecha/hora (hay conflicto).
    """
    conn = get_db_connection()
    if not conn:
        # Si no hay conexión, asumimos que SÍ hay conflicto por seguridad (no deja agendar)
        return True
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT dbo.fn_DoctorTieneConflicto(?, ?, ?)",
            id_doctor, fecha_cita, hora_inicio
        )
        row = cursor.fetchone()
        return bool(row[0]) if row else False
    except Exception as e:
        print(f"Error al validar conflicto de cita: {e}")
        return True
    finally:
        conn.close()


def fecha_cita_es_valida(fecha_cita: date) -> bool:
    """
    Llama a dbo.fn_FechaCitaValida.
    Regresa True si la fecha cumple la ventana permitida (mínimo 2 días,
    máximo 3 meses desde hoy, según la función en la BD).
    """
    conn = get_db_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT dbo.fn_FechaCitaValida(?)", fecha_cita)
        row = cursor.fetchone()
        return bool(row[0]) if row else False
    except Exception as e:
        print(f"Error al validar fecha de cita: {e}")
        return False
    finally:
        conn.close()


def paciente_tiene_cita_activa(id_paciente: int, id_doctor: int) -> bool:
    """
    Llama a dbo.fn_PacienteTieneCitaActiva.
    Regresa True si el paciente YA tiene una cita activa con ese doctor.
    """
    conn = get_db_connection()
    if not conn:
        return True
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT dbo.fn_PacienteTieneCitaActiva(?, ?)",
            id_paciente, id_doctor
        )
        row = cursor.fetchone()
        return bool(row[0]) if row else False
    except Exception as e:
        print(f"Error al validar cita activa del paciente: {e}")
        return True
    finally:
        conn.close()


def get_doctor_working_hours_data(id_doctor: int, dia_semana_num: int):
    """
    Obtiene Hora_Entrada y Hora_Salida del doctor para un día de la semana específico,
    usando las tablas reales Horario + Empleado_Horario + Doctores.

    dia_semana_num: 1=Lunes, 2=Martes, 3=Miércoles, 4=Jueves, 5=Viernes
    (según se guarda en Horario.Dia_Semana en la BD).
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """
        SELECT H.Hora_Entrada, H.Hora_Salida
        FROM Doctores D
        INNER JOIN Empleado_Horario EH ON D.Id_Empleado = EH.Id_Empleado
        INNER JOIN Horario H ON EH.Id_Horario = H.Id_Horario
        WHERE D.Id_Doctor = ?
          AND H.Dia_Semana = ?
          AND EH.Fecha_Inicio <= CAST(GETDATE() AS DATE)
          AND (EH.Fecha_Fin IS NULL OR EH.Fecha_Fin >= CAST(GETDATE() AS DATE))
        """
        cursor.execute(query, id_doctor, dia_semana_num)
        return cursor.fetchone()
    except pyodbc.Error as ex:
        print(f"Error al obtener horario laboral del doctor: {ex}")
        return None
    finally:
        if conn:
            conn.close()


def get_doctor_occupied_hours(id_doctor: int, fecha_cita: date):
    """Obtiene las horas ya ocupadas del doctor en una fecha, usando la tabla real Citas."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            fecha_str = fecha_cita.strftime('%Y-%m-%d')
            # Id_Estatus 1 y 2 = Agendada / Pagada (ajustar según tu tabla Estatus_Cita)
            query = """
            SELECT CONVERT(CHAR(8), Hora_Inicio, 108)
            FROM Citas
            WHERE Id_Doctor = ?
              AND Fecha_Cita = ?
              AND Id_Estatus IN (1, 2)
            """
            cursor.execute(query, id_doctor, fecha_str)
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()
    return []


def filtrar_horas_disponibles(event=None):
    global combo_doctor, date_entry_cita, combo_hora, doctores_data

    doctor_seleccionado = combo_doctor.get()
    id_doctor = doctores_data.get(doctor_seleccionado)

    fecha_cita = date_entry_cita.get_date()
    # Python: weekday() regresa 0=Lunes, 1=Martes, ..., 6=Domingo
    # BD: Dia_Semana guarda 1=Lunes, 2=Martes, 3=Miércoles, 4=Jueves, 5=Viernes
    # Por lo tanto, basta sumar 1 al valor de weekday() para obtener el número de la BD.
    dia_semana_num = fecha_cita.weekday() + 1

    todas_las_horas = generar_intervalo_horario()

    combo_hora.set('')
    combo_hora['values'] = []
    if not id_doctor:
        return

    # Si la fecha cae en sábado (weekday()=5 -> dia_semana_num=6) o domingo
    # (weekday()=6 -> dia_semana_num=7), no hay horario registrado (la BD
    # solo tiene 1 a 5), así que se marca directamente como día libre.
    if dia_semana_num > 5:
        combo_hora['values'] = ["Día libre"]
        combo_hora.set("Día libre")
        messagebox.showinfo("Información", "El doctor no labora en fin de semana.")
        return

    # --- FUNCIÓN AUXILIAR PARA MANEJAR FORMATOS DE TIEMPO ---
    def parse_time(time_data):
        """Convierte el dato de tiempo (time, timedelta, string) a datetime.time."""
        if isinstance(time_data, time):
            return time_data

        if isinstance(time_data, timedelta):
            total_seconds = int(time_data.total_seconds())
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            return time(hours % 24, minutes, seconds)

        time_str = str(time_data)

        try:
            time_str_cleaned = re.sub(r'\.(\d{6})\d+', r'.\1', time_str)
            return datetime.strptime(time_str_cleaned, '%H:%M:%S.%f').time()
        except ValueError:
            try:
                return datetime.strptime(time_str, '%H:%M:%S').time()
            except ValueError:
                raise ValueError(f"Formato de hora no reconocido: {time_str}")

    # --- FIN FUNCIÓN AUXILIAR ---

    # 1. Obtener horario laboral para ese día de la semana
    working_hours_data = get_doctor_working_hours_data(id_doctor, dia_semana_num)

    if not working_hours_data:
        # No tiene horario asignado ese día -> día libre
        combo_hora['values'] = ["Día libre"]
        combo_hora.set("Día libre")
        messagebox.showinfo("Información", "El doctor no tiene horario asignado ese día.")
        return

    hora_inicio_str, hora_fin_str = working_hours_data

    try:
        hora_inicio = parse_time(hora_inicio_str)
        hora_fin = parse_time(hora_fin_str)
    except Exception as e:
        messagebox.showerror("Error", f"Error al procesar el formato de horario del doctor: {e}")
        return

    # 2. Obtener horas ocupadas (citas existentes)
    horas_ocupadas = get_doctor_occupied_hours(id_doctor, fecha_cita)

    # 3. Filtrar las horas
    horas_disponibles = []
    for hora_str in todas_las_horas:
        hora_cita_time = datetime.strptime(hora_str, '%H:%M:%S').time()

        # Criterio A: Debe estar dentro del rango laboral
        if hora_cita_time >= hora_inicio and hora_cita_time < hora_fin:
            # Criterio B: NO debe estar ocupada
            if hora_str not in horas_ocupadas:
                horas_disponibles.append(hora_str)

    combo_hora['values'] = horas_disponibles

    if horas_disponibles:
        combo_hora.current(0)
    else:
        combo_hora.set("No disponible")
        messagebox.showinfo("Información", "El doctor no tiene horas disponibles en la fecha seleccionada.")


def buscar_especialidades():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT Id_Especialidad, Nombre FROM Especialidades ORDER BY Nombre")
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar especialidades: {e}")
            return []
        finally:
            conn.close()
    return []


def buscar_doctores_por_especialidad(id_especialidad):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            # El estatus del médico vive en Empleados.Estatus, no en Doctores
            query = """
            SELECT
                D.Id_Doctor,
                EM.Nombre,
                EM.Apellido_Pat,
                EM.Apellido_Mat
            FROM Doctores D
            INNER JOIN Empleados EM ON D.Id_Empleado = EM.Id_Empleado
            WHERE D.Id_Especialidad = ?
              AND EM.Estatus = 'Activo'
            ORDER BY EM.Apellido_Pat ASC
            """
            cursor.execute(query, id_especialidad)
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error BD", f"Error al cargar doctores: {e}")
            return []
        finally:
            conn.close()
    return []


def insertar_cita(id_paciente, id_doctor, fecha_cita, hora_cita):
    """Registra la cita y genera el PDF de la línea de pago (sin envío de correo)."""
    conn = get_db_connection()
    if not conn:
        messagebox.showerror("Error BD", "No se pudo conectar a la base de datos.")
        return

    try:
        cursor = conn.cursor()
        hora_inicio_obj = datetime.strptime(hora_cita, '%H:%M:%S').time()
        hora_fin_obj = (datetime.combine(date.today(), hora_inicio_obj) + timedelta(hours=1)).time()
        fecha_solicitud = datetime.now()
        id_estatus_inicial = 1  # Agendada, pendiente de pago

        # Información de la cita (consultorio, costo, especialidad, nombre de paciente)
        query_info = """
        SELECT C.Numero, ESP.Costo, ESP.Nombre, (P.Nombre + ' ' + P.Apellido_Pat)
        FROM Doctores D
        INNER JOIN Consultorio C ON D.Id_Consultorio = C.Id_Consultorio
        INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
        INNER JOIN Paciente P ON P.Id_Paciente = ?
        WHERE D.Id_Doctor = ?
        """
        cursor.execute(query_info, id_paciente, id_doctor)
        res = cursor.fetchone()

        num_consultorio = res[0] if res else "N/A"
        costo_consulta = float(res[1]) if res else 0.0
        nombre_esp = res[2] if res else "Especialidad"
        nombre_paciente = res[3] if res else "Paciente"

        # Inserción de la cita y obtener el folio generado
        query_insert = """
        INSERT INTO Citas (Id_Consultorio, Id_Doctor, Id_Paciente, Id_Estatus,
                            Fecha_Solicitud, Fecha_Cita, Hora_Inicio, Hora_Fin)
        OUTPUT INSERTED.Id_Cita
        VALUES ((SELECT Id_Consultorio FROM Doctores WHERE Id_Doctor = ?), ?, ?, ?, ?, ?, ?, ?)
        """
        cursor.execute(
            query_insert,
            id_doctor, id_doctor, id_paciente, id_estatus_inicial,
            fecha_solicitud, fecha_cita, hora_inicio_obj, hora_fin_obj
        )
        folio_row = cursor.fetchone()
        folio = folio_row[0] if folio_row else 0
        conn.commit()

        mensaje_aviso_politica = (
            f"RECUERDE QUE TIENE 8 HORAS PARA PAGAR LA CITA\n"
            f"LA POLITICA DE CANCELACION ES: \n"
            f"Cancelada por el doctor: Reembolso 100%\n"
            f"Cancelada por el paciente: \n"
            f"48 hrs Anticipacion. Reembolso 100%\n"
            f"24 hrs Anticipacion. Reembolso 50%\n"
            f"Menos de 24 hrs Anticipacion. Reembolso 0%\n"
        )
        # Crear resumen para mostrar
        fecha_hora_cita = datetime.combine(fecha_cita, hora_inicio_obj)
        resumen = (
            f"\n{'=' * 45}\n"
            f"       COMPROBANTE DE CITA REGISTRADA\n"
            f"{'=' * 45}\n"
            f" • Folio:          {int(folio)}\n"
            f" • Paciente:       {nombre_paciente}\n"
            f" • Especialidad:   {nombre_esp}\n"
            f" • Fecha y Hora:   {fecha_hora_cita.strftime('%d/%m/%Y %H:%M')}\n"
            f" • Consultorio:    {num_consultorio}\n"
            f" • Costo:          ${costo_consulta:.2f}\n"
            f"{'=' * 45}\n"
        )
        print(resumen)
        mensaje_final = resumen + mensaje_aviso_politica
        messagebox.showinfo("Registro Exitoso", mensaje_final)

        # Generar PDF de línea de pago (se queda local, ya no se envía por correo)
        ruta_pdf = f"comprobante_cita_{folio}.pdf"
        generar_linea_pago_pdf(folio, nombre_paciente, costo_consulta, ruta_pdf)

        messagebox.showinfo(
            "Comprobante generado",
            f"Se generó el comprobante de pago en:\n{ruta_pdf}"
        )

    except Exception as e:
        conn.rollback()
        messagebox.showerror("Error de Registro", f"No se pudo completar la operación:\n{e}")
    finally:
        conn.close()


def generar_intervalo_horario():
    horas = []
    for i in range(0, 24):
        horas.append(f"{i:02d}:00:00")
    return horas


def actualizar_doctores(event):
    global combo_doctor, especialiadades_data, doctores_data

    especialidad_seleccionada = combo_especialidad.get()
    id_especialidad = especialiadades_data.get(especialidad_seleccionada)

    combo_doctor.set('')
    combo_doctor['values'] = []
    doctores_data.clear()

    if not id_especialidad:
        return

    data = buscar_doctores_por_especialidad(id_especialidad)
    doctores_nombres = []
    for id_doc, nombre, ap_p, ap_m in data:
        nombre_completo = f"{nombre} {ap_p} {ap_m if ap_m else ''}".strip()
        doctores_nombres.append(nombre_completo)
        doctores_data[nombre_completo] = id_doc

    combo_doctor['values'] = doctores_nombres
    if doctores_nombres:
        combo_doctor.current(0)

    filtrar_horas_disponibles()


def cargar_especialidades():
    global combo_especialidad, especialiadades_data

    data = buscar_especialidades()

    nombres = []
    especialiadades_data.clear()

    for id_esp, nombre in data:
        nombres.append(nombre)
        especialiadades_data[nombre] = id_esp

    combo_especialidad['values'] = nombres
    if nombres:
        combo_especialidad.current(0)
        actualizar_doctores(None)


def validar_enviar_cita():
    global entry_paciente_id, combo_doctor, date_entry_cita, combo_hora, doctores_data

    id_paciente_input = entry_paciente_id.get().strip()

    if not id_paciente_input.isdigit():
        messagebox.showerror("Error", "Debe ingresar un ID de paciente numérico válido.")
        return

    id_paciente, nombre_paciente = obtener_paciente_por_id(int(id_paciente_input))

    if id_paciente is None:
        messagebox.showerror("Error", "No se encontró ningún paciente registrado con ese ID.")
        return

    # 2. Validación de Doctor
    doctor_seleccionado = combo_doctor.get()
    id_doctor = doctores_data.get(doctor_seleccionado)
    if not id_doctor:
        messagebox.showerror("Error", "Debe seleccionar un Doctor válido.")
        return

    # 3. Obtención de Fecha y Hora
    fecha_cita = date_entry_cita.get_date()  # Objeto date
    hora_seleccionada = combo_hora.get()

    if not hora_seleccionada or hora_seleccionada in ["Día libre", "No disponible", "Sin disponibilidad"]:
        messagebox.showerror("Error", "Debe seleccionar una hora válida para la cita.")
        return

    try:
        hora_obj = datetime.strptime(hora_seleccionada, '%H:%M:%S').time()
        fecha_hora_cita_obj = datetime.combine(fecha_cita, hora_obj)
    except Exception as e:
        messagebox.showerror("Error", f"Error al procesar la fecha y hora: {e}")
        return

    # 4. Validaciones lógicas usando las funciones definidas en la BD (dbo.fn_...)

    # Validar que la fecha esté dentro del rango permitido (fn_FechaCitaValida)
    if not fecha_cita_es_valida(fecha_cita):
        messagebox.showerror(
            "Error",
            "La fecha de la cita no es válida.\nDebe ser al menos 2 días después de hoy "
            "y no más de 3 meses adelante."
        )
        return

    # Verificar que el doctor esté activo (fn_DoctorActivo)
    if not doctor_esta_activo(id_doctor):
        messagebox.showerror("Error de Disponibilidad",
                              "El doctor seleccionado ya no se encuentra activo.")
        actualizar_doctores(None)
        return

    # Verificar que el paciente no tenga ya una cita activa con ese doctor (fn_PacienteTieneCitaActiva)
    if paciente_tiene_cita_activa(id_paciente, id_doctor):
        messagebox.showerror("Error", "El Paciente ya tiene una cita activa con ese doctor")
        return

    # Verificar que el doctor no tenga conflicto en esa fecha/hora (fn_DoctorTieneConflicto)
    if doctor_tiene_conflicto(id_doctor, fecha_cita, hora_obj):
        messagebox.showerror("Error", "El Doctor ya tiene una cita en esa fecha y hora")
        return

    # 5. Inserción final
    insertar_cita(id_paciente, id_doctor, fecha_cita, hora_seleccionada)


def crear_ventana(callback):
    global root, entry_paciente_id, combo_especialidad, combo_doctor, date_entry_cita, combo_hora

    # Configuración de la ventana principal
    root = tk.Toplevel()
    root.title("Programar Nueva Cita - Recepción")
    root.geometry("600x650")
    root.configure(bg="white")
    root.grab_set()

    ruta_cruz = os.path.join(
        os.path.dirname(__file__),
        "cruz.png"
    )

    root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
    root.iconphoto(False, root.logo_imagen)

    def finalizar_y_volver():
        root.destroy()
        if callback:
            callback()

    root.protocol("WM_DELETE_WINDOW", finalizar_y_volver)

    main_frame = tk.Frame(
        root,
        bg="white",
        padx=40,
        pady=20,
        relief="ridge",
        bd=20
    )
    main_frame.pack(expand=True, fill='both')


    tk.Label(
        main_frame,
        text="AGENDAR CITA MÉDICA",
        font=('Arial', 18, 'bold'),
        fg="black",
        bg="white"
    ).pack(pady=(0, 20))

    # 1. ID DEL PACIENTE (ya no se usa correo)
    tk.Label(main_frame, text="ID del Paciente:", fg="black", bg="white").pack(anchor='w')
    entry_paciente_id = tk.Entry(main_frame, font=('Arial', 10))
    entry_paciente_id.pack(fill='x', pady=5)

    # 2. ESPECIALIDAD
    tk.Label(main_frame, text="Especialidad:", fg="black", bg="white").pack(anchor='w')
    combo_especialidad = ttk.Combobox(main_frame, state="readonly", font=('Arial', 10))
    combo_especialidad.pack(fill='x', pady=5)
    combo_especialidad.bind("<<ComboboxSelected>>", actualizar_doctores)

    # 3. DOCTOR
    tk.Label(main_frame, text="Médico:", fg="black", bg="white").pack(anchor='w')
    combo_doctor = ttk.Combobox(main_frame, state="readonly", font=('Arial', 10))
    combo_doctor.pack(fill='x', pady=5)
    combo_doctor.bind("<<ComboboxSelected>>", filtrar_horas_disponibles)

    # 4. FECHA
    tk.Label(main_frame, text="Fecha:", fg="black", bg="white").pack(anchor='w')
    min_d = date.today() + timedelta(days=2)
    max_d = date.today() + timedelta(days=90)

    date_entry_cita = DateEntry(main_frame, mindate=min_d, maxdate=max_d,
                                 locale='es_ES', date_pattern='dd-mm-yyyy',
                                 state='readonly')
    date_entry_cita.pack(fill='x', pady=5)
    date_entry_cita.bind("<<DateEntrySelected>>", filtrar_horas_disponibles)

    # 5. HORA
    tk.Label(main_frame, text="Horarios Disponibles:", fg="black", bg="white").pack(anchor='w')
    combo_hora = ttk.Combobox(main_frame, state="readonly", font=('Arial', 10))
    combo_hora.pack(fill='x', pady=5)

    # 6. BOTÓN DE ACCIÓN
    btn_guardar = tk.Button(main_frame, text="CONFIRMAR CITA",
                             font=('Arial', 11, 'bold'), bg="#91d7ae", fg="#000000",
                             pady=12, command=validar_enviar_cita)
    btn_guardar.pack(fill='x', pady=30)

    # Carga inicial de datos
    cargar_especialidades()

    root.mainloop()


if __name__ == "__main__":
    crear_ventana(None)
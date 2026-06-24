from Vistas.Doctor.HistorialCita import *
from Vistas.Doctor.Receta import *
from Vistas.Doctor.RecetaEmitida import *
from Vistas.Doctor.buscarPaciente import *
from Vistas.Doctor.SolicitarCancelacionP import GestionCitasDoctor

import os


def obtener_nombre_medico(id_doctor):
    """Obtiene el nombre completo del doctor."""

    conn = get_db_connection()
    nombre = "Médico"

    if conn:
        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    E.Nombre + ' ' +
                    E.Apellido_Pat + ' ' +
                    ISNULL(E.Apellido_Mat,'')
                FROM Doctores D
                INNER JOIN Empleados E
                    ON D.Id_Empleado = E.Id_Empleado
                WHERE D.Id_Doctor = ?
            """, (id_doctor,))

            resultado = cursor.fetchone()

            if resultado:
                nombre = resultado[0]

        except Exception as e:
            print("Error al obtener nombre del médico:", e)

        finally:
            conn.close()

    return nombre


def obtener_id_doctor_por_empleado(id_empleado):
    """
    Obtiene el Id_Doctor a partir del Id_Empleado.
    """

    try:

        conexion = get_db_connection()

        if not conexion:
            return None

        cursor = conexion.cursor()

        consulta = """
        SELECT D.Id_Doctor
        FROM Doctores D
        INNER JOIN Empleados E
            ON D.Id_Empleado = E.Id_Empleado
        WHERE E.Id_Empleado = ?
        """

        cursor.execute(consulta, (id_empleado,))

        resultado = cursor.fetchone()

        cursor.close()
        conexion.close()

        if resultado:
            return resultado[0]

        return None

    except Exception as e:
        print("Error al obtener Id_Doctor:", e)
        return None


class MenuMedico:

    def __init__(self, root, id_empleado):

        self.root = root
        self.id_empleado = id_empleado

        self.id_doctor = obtener_id_doctor_por_empleado(
            self.id_empleado
        )

        if self.id_doctor is None:
            messagebox.showerror(
                "Error",
                f"No existe un doctor asociado al empleado {id_empleado}"
            )

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "../Recepcionista/cruz.png"
        )

        self.root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.root.iconphoto(False, self.root.logo_imagen)

        self.root.title("Menú Principal - Médico")
        self.root.geometry("700x650")
        self.root.configure(bg="#000000")

        self.main_frame = tk.Frame(
            self.root,
            bg="white",
            padx=40,
            pady=20,
            relief= "ridge",
            bd= 20
        )

        self.main_frame.pack(
            expand=True,
            fill="both"
        )

        nombre_medico = obtener_nombre_medico(
            self.id_doctor
        )

        self.lbl_titulo = tk.Label(
            self.main_frame,
            text=f"DR. {nombre_medico.upper()}",
            font=("Arial", 20, "bold"),
            fg="black",
            bg="white"
        )

        self.lbl_titulo.pack(
            pady=(0, 30)
        )

        estilo = {
            "font": ("Segoe UI", 14, "bold"),
            "bg": "#3498DB",
            "fg": "white",
            "activebackground": "#2980B9",
            "activeforeground": "white",
            "relief": "flat",
            "width": 42,
            "pady": 22,
            "cursor": "hand2",
            "bd": 0
        }

        self.btn_recetas_emitidas = tk.Button(
            self.main_frame,
            text="Mostrar recetas emitidas",
            command=self.accion_recetas_emitidas,
            **estilo
        )

        self.btn_recetas_emitidas.pack(pady=5)

        self.btn_historial_medico = tk.Button(
            self.main_frame,
            text="Mostrar historial médico de pacientes",
            command=self.accion_historial_medico,
            **estilo
        )

        self.btn_historial_medico.pack(pady=5)

        self.btn_cancelar_cita = tk.Button(
            self.main_frame,
            text="Solicitar cancelación de una cita",
            command=self.accion_cancelar_cita,
            **estilo
        )

        self.btn_cancelar_cita.pack(pady=5)

        self.btn_generar_receta = tk.Button(
            self.main_frame,
            text="Generar receta",
            command=self.accion_generar_receta,
            **estilo
        )

        self.btn_generar_receta.pack(pady=5)

        self.btn_mostrar_citas = tk.Button(
            self.main_frame,
            text="Mostrar citas del médico",
            command=self.accion_mostrar_citas,
            **estilo
        )

        self.btn_mostrar_citas.pack(pady=5)

    def regresar_al_menu(self):
        self.root.deiconify()

    def accion_recetas_emitidas(self):

        nombre = obtener_nombre_medico(
            self.id_doctor
        )

        self.root.withdraw()

        VentanaRecetasEmitidas(
            self.root,
            self.id_doctor,
            nombre,
            self.regresar_al_menu
        )

    def accion_historial_medico(self):

        self.root.withdraw()

        VentanaBusquedaPacientes(
            self.root,
            self.regresar_al_menu
        )

    def accion_cancelar_cita(self):

        self.root.withdraw()

        GestionCitasDoctor(
            self.id_doctor,
            self.regresar_al_menu
        )

    def accion_generar_receta(self):

        self.root.withdraw()

        recetasDoctor(
            self.root,
            self.id_doctor,
            self.regresar_al_menu
        )

    def accion_mostrar_citas(self):

        self.root.withdraw()

        citasDoctor(
            self.root,
            self.id_doctor,
            self.regresar_al_menu
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = MenuMedico(root, 1) #35 Número de empleado del médico
    root.mainloop()
    #'doctorPruebaFinal', '12345678', 'doctorPF@test.com'); cardiologia
    #doctor1@test.com 12345678Mtz&
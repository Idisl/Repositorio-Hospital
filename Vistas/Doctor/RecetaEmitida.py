import tkinter as tk
from tkinter import ttk
from ConexionBD.conexion import *


class VentanaRecetasEmitidas:
    def __init__(self, parent, id_doctor, nombre_medico, callback = None):
        self.window = tk.Toplevel(parent)
        self.window.title("Recetas Emitidas")
        self.window.geometry("1000x600")
        self.id_doctor = id_doctor
        self.callback = callback

        # Protocolo para cuando cierren la ventana (X roja o botón cerrar)
        self.window.protocol("WM_DELETE_WINDOW", self.finalizar)

        header = tk.Frame(self.window, bg="#34495e", pady=10)
        header.pack(fill="x")
        tk.Label(header, text=f"HISTORIAL DE RECETAS - DR. {nombre_medico}",
                 fg="white", bg="#34495e", font=("Arial", 11, "bold")).pack()

        # Crear un Text widget para mostrar los detalles de las recetas
        self.text_widget = tk.Text(self.window, wrap=tk.WORD, height=20, width=120)
        self.text_widget.pack(fill="both", expand=True, padx=20, pady=20)

        # Bloquear el cuadro de texto (solo lectura)
        self.text_widget.config(state=tk.DISABLED)

        self.cargar_recetas()

    def cargar_recetas(self):

        conn = get_db_connection()

        if not conn:
            return

        try:

            cursor = conn.cursor()

            query = """
                    SELECT R.Id_Receta, \
                           R.Fecha, \

                           P.Nombre + ' ' + \
                           P.Apellido_Pat + ' ' + \
                           ISNULL(P.Apellido_Mat, '') AS Paciente, \

                           R.Diagnostico, \
                           R.Tratamiento, \
                           R.Medicamentos, \
                           R.Observaciones

                    FROM Receta R

                             INNER JOIN Citas C
                                        ON R.Id_Cita = C.Id_Cita

                             INNER JOIN Paciente P
                                        ON C.Id_Paciente = P.Id_Paciente

                    WHERE C.Id_Doctor = ?

                    ORDER BY R.Fecha DESC \
                    """

            cursor.execute(query, (self.id_doctor,))

            self.text_widget.config(state=tk.NORMAL)
            self.text_widget.delete("1.0", tk.END)

            recetas = cursor.fetchall()

            if not recetas:
                self.text_widget.insert(
                    tk.END,
                    "No existen recetas registradas."
                )

            for row in recetas:
                fecha = (
                    row[1].strftime("%d/%m/%Y")
                    if row[1]
                    else "Sin fecha"
                )

                texto = f"""
    =========================================
    RECETA #{row[0]}

    Fecha: {fecha}

    Paciente:
    {row[2]}

    Diagnóstico:
    {row[3]}

    Tratamiento:
    {row[4]}

    Medicamentos:
    {row[5]}

    Observaciones:
    {row[6]}

    =========================================

    """

                self.text_widget.insert(
                    tk.END,
                    texto
                )

            self.text_widget.config(state=tk.DISABLED)

        except Exception as e:

            self.text_widget.config(state=tk.NORMAL)
            self.text_widget.delete("1.0", tk.END)

            self.text_widget.insert(
                tk.END,
                f"Error al cargar recetas:\n\n{e}"
            )

            self.text_widget.config(state=tk.DISABLED)

        finally:

            conn.close()

    def finalizar(self):
        self.window.destroy()  # Destruye la ventana secundaria
        self.callback()
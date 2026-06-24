import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ConexionBD.conexion import get_db_connection


# =========================================
# CARGAR PACIENTES (CON BÚSQUEDA)
# =========================================
def cargar_tabla_pacientes(tree, filtro=""):
    for item in tree.get_children():
        tree.delete(item)

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            query = """
            SELECT 
                P.Id_Paciente,
                P.Nombre,
                P.Apellido_Pat,
                P.Apellido_Mat
            FROM Paciente P
            """

            params = []
            if filtro:
                query += """
                WHERE 
                    CAST(P.Id_Paciente AS VARCHAR) LIKE ?
                    OR P.Nombre LIKE ?
                    OR P.Apellido_Pat LIKE ?
                    OR P.Apellido_Mat LIKE ?
                """
                like = f"%{filtro}%"
                params.extend([like, like, like, like])

            query += " ORDER BY P.Apellido_Pat ASC"
            cursor.execute(query, params)

            for r in cursor.fetchall():
                nombre = f"{r[1]} {r[2]} {r[3] if r[3] else ''}".strip()
                tree.insert("", "end", values=(r[0], nombre))

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los pacientes: {e}")
        finally:
            conn.close()


# =========================================
# CONSULTA DE CITAS POR PACIENTE
# =========================================
def obtener_citas_paciente_db(id_paciente):
    conn = get_db_connection()
    citas = []
    if conn:
        cursor = conn.cursor()
        try:
            query = """
            SELECT 
                C.Id_Cita,
                E.Nombre + ' ' + E.Apellido_Pat + ' ' + ISNULL(E.Apellido_Mat,'')  AS Doctor,
                C.Fecha_Cita,
                C.Hora_Inicio,
                EC.Nombre AS Estatus,
                ESP.Costo
            FROM Citas C
            INNER JOIN Doctores D ON C.Id_Doctor = D.Id_Doctor
            INNER JOIN Empleados E ON D.Id_Empleado = E.Id_Empleado
            INNER JOIN Estatus_Cita EC ON C.Id_Estatus = EC.Id_Estatus
            INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
            WHERE C.Id_Paciente = ?
            ORDER BY C.Fecha_Cita DESC, C.Hora_Inicio DESC
            """
            cursor.execute(query, (id_paciente,))
            citas = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error SQL", f"Detalle del error: {e}")
        finally:
            conn.close()
    return citas


# =========================================
# VENTANA DE HISTORIAL DE CITAS
# =========================================
def ventana_citas_paciente(id_paciente, nombre_paciente, ventana_busqueda):
    ventana = tk.Toplevel()
    ventana.title(f"Historial - {nombre_paciente}")
    ventana.geometry("900x550")

    def volver():
        ventana.destroy()
        ventana_busqueda.deiconify()

    ventana.protocol("WM_DELETE_WINDOW", volver)

    ttk.Label(
        ventana,
        text=f"Historial de Citas - {nombre_paciente}",
        font=("Arial", 14, "bold"),
        padding=10
    ).pack()

    frame = ttk.Frame(ventana, padding="10")
    frame.pack(fill="both", expand=True)

    columnas = ("ID Cita", "Doctor", "Fecha", "Hora", "Estatus", "Costo")
    tree = ttk.Treeview(frame, columns=columnas, show="headings")

    anchos = {"ID Cita": 70, "Doctor": 200, "Fecha": 110,
              "Hora": 80, "Estatus": 200, "Costo": 90}
    for col in columnas:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=anchos.get(col, 120))

    tree.pack(fill="both", expand=True)

    # Colores por estatus (deben coincidir con los valores en Estatus_Cita.Nombre)
    tree.tag_configure("Agendada",          background="#FFF3CD")  # Amarillo
    tree.tag_configure("Pendiente",         background="#D1E7FF")  # Azul claro
    tree.tag_configure("Pagada",            background="#C3E6CB")  # Verde claro
    tree.tag_configure("Atendida",          background="#D4EDEC")  # Verde
    tree.tag_configure("No acudió",         background="#E5E2E4")  # Gris
    tree.tag_configure("Cancelada",         background="#F8D7DA")  # Rojo tenue

    citas = obtener_citas_paciente_db(id_paciente)

    for c in citas:
        # c: (Id_Cita, Doctor, Fecha_Cita, Hora_Inicio, Estatus, Costo)
        fecha  = c[2].strftime('%d/%m/%Y') if c[2] else "N/A"
        hora   = str(c[3])[:5] if c[3] else "N/A"   # HH:MM
        costo  = f"${c[5]:.2f}" if c[5] is not None else "N/A"
        estatus = c[4] or ""

        tree.insert(
            "", "end",
            values=(c[0], c[1], fecha, hora, estatus, costo),
            tags=(estatus,)
        )

    btn_volver = tk.Button(
        ventana, text="VOLVER A SELECCIÓN",
        command=volver, bg="#607D8B", fg="white", pady=7
    )
    btn_volver.pack(pady=15)


# =========================================
# VENTANA PRINCIPAL DE BÚSQUEDA
# =========================================
def crear_ventana_pacientes(callback=None):
    root = tk.Toplevel()
    root.title("Gestión de Pacientes")
    root.geometry("650x500")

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

    frame = ttk.Frame(root, padding="20")
    frame.pack(fill="both", expand=True)

    ttk.Label(
        frame,
        text="Seleccione un paciente para ver su historial",
        font=("Arial", 11, "bold")
    ).pack(pady=(0, 15))

    frame_busqueda = ttk.Frame(frame)
    frame_busqueda.pack(fill="x", pady=(0, 10))
    ttk.Label(frame_busqueda, text="Buscar:").pack(side="left")
    entry_buscar = ttk.Entry(frame_busqueda)
    entry_buscar.pack(side="left", fill="x", expand=True, padx=5)

    columnas = ("ID", "Nombre Completo")
    tree = ttk.Treeview(frame, columns=columnas, show="headings", height=12)
    tree.heading("ID", text="ID Paciente")
    tree.heading("Nombre Completo", text="Nombre del Paciente")
    tree.column("ID", width=100, anchor="center")
    tree.pack(fill="both", expand=True)

    def abrir_historial():
        seleccionado = tree.selection()
        if not seleccionado:
            messagebox.showwarning("Atención", "Seleccione un paciente de la tabla")
            return
        valores = tree.item(seleccionado)["values"]
        root.withdraw()
        ventana_citas_paciente(valores[0], valores[1], root)

    entry_buscar.bind(
        "<KeyRelease>",
        lambda e: cargar_tabla_pacientes(tree, entry_buscar.get().strip())
    )

    btn_ver = tk.Button(
        frame,
        text="VER HISTORIAL DE CITAS",
        command=abrir_historial,
        bg="#4CAF50", fg="white",
        font=("Arial", 10, "bold"),
        pady=10
    )
    btn_ver.pack(fill="x", pady=15)

    cargar_tabla_pacientes(tree)


# =========================================
# PRUEBA STANDALONE
# =========================================
if __name__ == "__main__":
    main_root = tk.Tk()
    main_root.withdraw()
    crear_ventana_pacientes(lambda: main_root.destroy())
    main_root.mainloop()
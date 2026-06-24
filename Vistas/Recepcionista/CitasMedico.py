import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ConexionBD.conexion import get_db_connection


def cargar_tabla_doctores(tree, filtro=""):
    """Carga doctores con opción de filtrado por ID o nombre."""
    for item in tree.get_children():
        tree.delete(item)

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            query = """
            SELECT D.Id_Doctor,
                   E.Nombre,
                   E.Apellido_Pat,
                   E.Apellido_Mat
            FROM Doctores D
            INNER JOIN Empleados E ON D.Id_Empleado = E.Id_Empleado
            """
            params = []
            if filtro:
                query += """
                WHERE (
                    CAST(D.Id_Doctor AS VARCHAR) LIKE ?
                    OR E.Nombre LIKE ?
                    OR E.Apellido_Pat LIKE ?
                    OR E.Apellido_Mat LIKE ?
                )
                """
                like = f"%{filtro}%"
                params.extend([like, like, like, like])

            query += " ORDER BY E.Apellido_Pat ASC"
            cursor.execute(query, params)

            for r in cursor.fetchall():
                nombre_completo = f"{r[1]} {r[2]} {r[3] if r[3] else ''}".strip()
                tree.insert("", "end", values=(r[0], nombre_completo))
                
            print(f"✅ Doctores cargados: {len(tree.get_children())}")
            
        except Exception as e:
            print(f"❌ Error cargando doctores: {e}")
            messagebox.showerror("Error", f"No se pudo cargar la lista: {e}")
        finally:
            conn.close()


def obtener_citas_db(id_doctor):
    """Obtiene citas filtradas por doctor con estatus 'Agendada' o 'Pagada'."""
    print(f"🔍 Buscando citas para doctor ID: {id_doctor}")
    
    conn = get_db_connection()
    citas = []
    if conn:
        cursor = conn.cursor()
        try:
            # ✅ PRIMERO: Verificar qué estatus existen
            cursor.execute("SELECT Id_Estatus, Nombre FROM Estatus_Cita")
            estatus_disponibles = cursor.fetchall()
            print("📋 Estatus disponibles en BD:")
            for est in estatus_disponibles:
                print(f"   ID: {est[0]}, Nombre: '{est[1]}'")
            
            # ✅ SEGUNDO: Consulta corregida con JOIN a Doctores
            query = """
            SELECT 
                C.Id_Cita,
                P.Nombre + ' ' + P.Apellido_Pat + ' ' + ISNULL(P.Apellido_Mat, '') AS Paciente,
                C.Fecha_Cita,
                C.Hora_Inicio,
                EC.Nombre AS Estatus,
                ESP.Costo
            FROM Citas C
            INNER JOIN Paciente P ON C.Id_Paciente = P.Id_Paciente
            INNER JOIN Estatus_Cita EC ON C.Id_Estatus = EC.Id_Estatus
            INNER JOIN Doctores D ON C.Id_Doctor = D.Id_Doctor
            INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
            WHERE C.Id_Doctor = ?
              AND EC.Nombre IN ('Agendada', 'Pagada', 'Pendiente')
            ORDER BY C.Fecha_Cita ASC, C.Hora_Inicio ASC
            """
            
            print(f"📝 Ejecutando consulta para doctor {id_doctor}")
            cursor.execute(query, (id_doctor,))
            citas = cursor.fetchall()
            
            print(f"✅ Citas encontradas: {len(citas)}")
            for c in citas:
                print(f"   Cita ID: {c[0]}, Paciente: {c[1]}, Estatus: {c[4]}")
                
        except Exception as e:
            print(f"❌ Error en consulta de citas: {e}")
            import traceback
            traceback.print_exc()
        finally:
            conn.close()
    else:
        print("❌ No se pudo conectar a la BD")
        
    return citas


def obtener_citas_db_alternativo(id_doctor):
    """Versión alternativa que muestra TODAS las citas del doctor sin filtrar por estatus."""
    print(f"🔍 Buscando TODAS las citas para doctor ID: {id_doctor}")
    
    conn = get_db_connection()
    citas = []
    if conn:
        cursor = conn.cursor()
        try:
            # Consulta sin filtrar por estatus (para debugging)
            query = """
            SELECT 
                C.Id_Cita,
                P.Nombre + ' ' + P.Apellido_Pat + ' ' + ISNULL(P.Apellido_Mat, '') AS Paciente,
                C.Fecha_Cita,
                C.Hora_Inicio,
                EC.Nombre AS Estatus,
                ESP.Costo
            FROM Citas C
            INNER JOIN Paciente P ON C.Id_Paciente = P.Id_Paciente
            INNER JOIN Estatus_Cita EC ON C.Id_Estatus = EC.Id_Estatus
            INNER JOIN Doctores D ON C.Id_Doctor = D.Id_Doctor
            INNER JOIN Especialidades ESP ON D.Id_Especialidad = ESP.Id_Especialidad
            WHERE C.Id_Doctor = ?
            ORDER BY C.Fecha_Cita ASC, C.Hora_Inicio ASC
            """
            
            cursor.execute(query, (id_doctor,))
            citas = cursor.fetchall()
            
            print(f"✅ TODAS las citas encontradas: {len(citas)}")
            for c in citas:
                print(f"   Cita ID: {c[0]}, Paciente: {c[1]}, Estatus: {c[4]}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            conn.close()
            
    return citas


# --- VENTANAS DE LA INTERFAZ ---

def ventana_mostrar_citas_medico(id_doctor, nombre_doctor, ventana_busqueda):
    """Ventana que muestra las citas y restaura la búsqueda al cerrarse."""
    ventana_citas = tk.Toplevel()
    ventana_citas.title(f"Citas del Dr. {nombre_doctor}")
    ventana_citas.geometry("850x550")

    def volver_a_busqueda():
        ventana_citas.destroy()
        ventana_busqueda.deiconify()

    ventana_citas.protocol("WM_DELETE_WINDOW", volver_a_busqueda)

    tk.Label(ventana_citas, text=f"Citas del Médico: {nombre_doctor}",
             font=("Arial", 14, "bold"), pady=15).pack()

    frame_tabla = ttk.Frame(ventana_citas, padding="10")
    frame_tabla.pack(fill="both", expand=True)

    columnas = ("ID", "Paciente", "Fecha", "Hora Inicio", "Estatus", "Costo")
    tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

    anchos = {"ID": 60, "Paciente": 200, "Fecha": 110,
              "Hora Inicio": 100, "Estatus": 110, "Costo": 90}
    for col in columnas:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=anchos.get(col, 120))

    scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ✅ Obtener citas (primero con filtro, si no hay, probar sin filtro)
    datos = obtener_citas_db(id_doctor)
    
    # Si no hay citas con los estatus filtrados, intentar sin filtro
    if not datos:
        print("⚠️ No se encontraron citas con estatus 'Agendada', 'Pagada', 'Pendiente'")
        print("🔄 Intentando obtener TODAS las citas del doctor...")
        datos = obtener_citas_db_alternativo(id_doctor)
        
        if not datos:
            # Mostrar mensaje en la tabla
            tree.insert("", "end", values=("", "No hay citas para este médico", "", "", "", ""))
            # Mostrar advertencia al usuario
            messagebox.showinfo("Información", 
                               f"El Dr. {nombre_doctor} no tiene citas registradas.\n\n"
                               f"Verifica que:\n"
                               f"1. El doctor tenga citas en la BD\n"
                               f"2. Los estatus sean correctos\n"
                               f"3. El ID del doctor sea el correcto")
    
    # Insertar datos en la tabla
    for d in datos:
        try:
            fecha = d[2].strftime('%d/%m/%Y') if hasattr(d[2], 'strftime') else str(d[2])
            hora = str(d[3])[:5] if d[3] else "N/A"
            costo = f"${d[5]:.2f}" if d[5] is not None else "N/A"
            tree.insert("", "end", values=(d[0], d[1], fecha, hora, d[4], costo))
        except Exception as e:
            print(f"Error insertando fila: {e}")

    btn_volver = tk.Button(ventana_citas, text="VOLVER A BÚSQUEDA",
                           command=volver_a_busqueda,
                           bg="#607D8B", fg="white", pady=5)
    btn_volver.pack(pady=10)


def seleccionar_y_abrir(tree, ventana_actual):
    """Valida selección, oculta la búsqueda y abre citas."""
    item = tree.selection()
    if not item:
        messagebox.showwarning("Atención", "Seleccione un doctor de la tabla")
        return

    valores = tree.item(item)['values']
    print(f"👨‍⚕️ Doctor seleccionado: ID={valores[0]}, Nombre={valores[1]}")
    
    ventana_actual.withdraw()
    ventana_mostrar_citas_medico(valores[0], valores[1], ventana_actual)


def crear_ventana_medico(callback=None):
    """Ventana de búsqueda de doctores."""
    ventana_busqueda = tk.Toplevel()
    ventana_busqueda.title("Gestión de Citas por Médico")
    ventana_busqueda.geometry("600x500")

    ruta_cruz = os.path.join(
        os.path.dirname(__file__),
        "cruz.png"
    )

    ventana_busqueda.logo_imagen = tk.PhotoImage(file=ruta_cruz)
    ventana_busqueda.iconphoto(False, ventana_busqueda.logo_imagen)

    ventana_busqueda.configure(bg="#000000")

    def finalizar_y_volver_menu():
        ventana_busqueda.destroy()
        if callback:
            callback()

    ventana_busqueda.protocol("WM_DELETE_WINDOW", finalizar_y_volver_menu)

    main_frame = ttk.Frame(ventana_busqueda, padding="20")
    main_frame.pack(fill="both", expand=True)

    tk.Label(main_frame, text="Buscar Médico (ID o Nombre):").pack(anchor="w")
    entry_buscar = ttk.Entry(main_frame)
    entry_buscar.pack(fill="x", pady=(5, 15))

    columnas = ("ID", "Nombre Completo")
    tree_docs = ttk.Treeview(main_frame, columns=columnas, show="headings", height=10)
    tree_docs.heading("ID", text="ID Doctor")
    tree_docs.heading("Nombre Completo", text="Nombre del Médico")
    tree_docs.column("ID", width=80, anchor="center")
    tree_docs.pack(fill="both", expand=True)

    def filtrar(event):
        cargar_tabla_doctores(tree_docs, entry_buscar.get().strip())

    entry_buscar.bind("<KeyRelease>", filtrar)

    btn_ver = tk.Button(main_frame, text="VER AGENDA DEL MÉDICO",
                        command=lambda: seleccionar_y_abrir(tree_docs, ventana_busqueda),
                        bg="#2196F3", fg="white", font=("Arial", 10, "bold"), pady=10)
    btn_ver.pack(fill="x", pady=(20, 0))

    cargar_tabla_doctores(tree_docs)


# --- INICIO DE APLICACIÓN (PARA PRUEBAS) ---
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()

    def on_back_to_menu():
        print("Regresando al menú principal...")
        root.destroy()

    crear_ventana_medico(on_back_to_menu)
    root.mainloop()
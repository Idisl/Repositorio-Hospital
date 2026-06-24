import sys
import os
import tkinter as tk
from tkinter import messagebox

# Agregar ruta de la carpeta principal
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Importar solo los módulos que existen
try:
    from ConexionBD.conexion import get_db_connection
    print("✅ ConexionBD importado")
except Exception as e:
    print(f"⚠️ Error importando ConexionBD: {e}")
    get_db_connection = None

# Importar módulos (con manejo de errores)
modulos = {}
lista_modulos = [
    'RegistroCitasV2',
    'DarAltaUsuario',
    'altaBajaDoctor',
    'CitasMedico',
    'CitasPaciente',
    'EmitirTicket',
    'GestionarCita',
    'ConsultarBitacora',
    'BitacoraEsatusCita'
]

for nombre in lista_modulos:
    try:
        modulos[nombre] = __import__(nombre)
        print(f"✅ {nombre} importado")
    except Exception as e:
        print(f"⚠️ No se pudo importar {nombre}: {e}")
        modulos[nombre] = None


class MenuRecepcionista:
    def __init__(self, root, id_empleado):
        self.root = root
        self.id_empleado = id_empleado
        self.root.title("Menú Principal - Recepcionista")
        self.root.geometry("700x650")
        self.root.configure(bg="#3498DB")

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        root.iconphoto(False, root.logo_imagen)

        # --- Canvas + Scrollbar ---
        contenedor = tk.Frame(self.root, bg="#3498DB")
        contenedor.pack(expand=True, fill='both')

        self.canvas = tk.Canvas(contenedor, bg="#3498DB", highlightthickness=0)
        scrollbar = tk.Scrollbar(contenedor, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", expand=True, fill="both")

        # Contenedor principal (ahora dentro del canvas)
        self.main_frame = tk.Frame(self.canvas, bg="white", relief="groove", bd=20, padx=40, pady=20)
        self.ventana_frame = self.canvas.create_window((0, 0), window=self.main_frame, anchor="nw")

        # Actualizar región de scroll cuando cambia el contenido
        self.main_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        # Hacer que el frame interno ocupe todo el ancho del canvas
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.ventana_frame, width=e.width)
        )

        # Rueda del mouse SOLO mientras el cursor está sobre este canvas
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", _on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

        # Título
        tk.Label(
            self.main_frame,
            text="MENÚ PRINCIPAL RECEPCIONISTA",
            font=('Arial', 20, 'bold'),
            fg="black",
            bg="white"
        ).pack(pady=(0, 30))

        # Botones (todos con comandos seguros)
        botones = [
            ("Dar de alta un nuevo usuario", self.accion_alta_usuario),
            ("Generar cita", self.accion_generar_cita),
            ("Dar de alta/baja un doctor", self.accion_gestion_doctor),
            ("Mostrar citas Medico", self.accion_citas_medico),
            ("Emitir ticket de compra", self.accion_emitir_ticket),
            ("Visualizar citas paciente", self.accion_citas_paciente),
            ("Gestionar citas", self.accion_gestionar_citas),
            ("Consultar Bitácora", self.accion_consultar_bitacora),
            ("Consultar Estatus Cita", self.accion_estatus_cita),
        ]

        for texto, comando in botones:
            tk.Button(
                self.main_frame,
                text=texto,
                command=comando,
                font=('Arial', 12),
                bg="#3498DB",
                fg="white",
                relief='flat',
                width=40,
                pady=10,
                cursor='hand2'
            ).pack(pady=5)

    def regresar_al_menu(self):
        self.root.deiconify()

    def accion_generica(self, nombre_modulo, clase=None):
        """Función genérica para abrir ventanas con manejo de errores"""
        try:
            if modulos.get(nombre_modulo):
                if clase:
                    # Si se especifica una clase
                    ventana = getattr(modulos[nombre_modulo], clase)
                    ventana(self.root, self.regresar_al_menu)
                else:
                    # Si es una función
                    modulos[nombre_modulo].crear_ventana(self.regresar_al_menu)
            else:
                messagebox.showinfo("Info", f"Módulo {nombre_modulo} no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_alta_usuario(self):
        self.root.withdraw()
        try:
            if modulos.get('DarAltaUsuario'):
                # Asumiendo que la clase se llama AltaRolWindow
                modulos['DarAltaUsuario'].AltaRolWindow(self.root, self.regresar_al_menu)
            else:
                messagebox.showinfo("Info", "Módulo DarAltaUsuario no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_generar_cita(self):
        self.root.withdraw()
        try:
            if modulos.get('RegistroCitasV2'):
                # Asumiendo que la función se llama crear_ventana
                if hasattr(modulos['RegistroCitasV2'], 'crear_ventana'):
                    modulos['RegistroCitasV2'].crear_ventana(self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Función crear_ventana no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo RegistroCitasV2 no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_gestion_doctor(self):
        self.root.withdraw()
        try:
            if modulos.get('altaBajaDoctor'):
                if hasattr(modulos['altaBajaDoctor'], 'GestionDoctorWindow'):
                    modulos['altaBajaDoctor'].GestionDoctorWindow(self.root, self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Clase GestionDoctorWindow no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo altaBajaDoctor no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_citas_medico(self):
        self.root.withdraw()
        try:
            if modulos.get('CitasMedico'):
                if hasattr(modulos['CitasMedico'], 'crear_ventana_medico'):
                    modulos['CitasMedico'].crear_ventana_medico(self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Función crear_ventana_medico no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo CitasMedico no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_emitir_ticket(self):
        self.root.withdraw()
        try:
            if modulos.get('EmitirTicket'):
                if hasattr(modulos['EmitirTicket'], 'ventana_venta'):
                    modulos['EmitirTicket'].ventana_venta(self.id_empleado, self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Función ventana_venta no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo EmitirTicket no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_citas_paciente(self):
        self.root.withdraw()
        try:
            if modulos.get('CitasPaciente'):
                if hasattr(modulos['CitasPaciente'], 'crear_ventana_pacientes'):
                    modulos['CitasPaciente'].crear_ventana_pacientes(self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Función crear_ventana_pacientes no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo CitasPaciente no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_gestionar_citas(self):
        self.root.withdraw()
        try:
            if modulos.get('GestionarCita'):
                if hasattr(modulos['GestionarCita'], 'GestionCitas'):
                    modulos['GestionarCita'].GestionCitas(self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Clase GestionCitas no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo GestionarCita no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_consultar_bitacora(self):
        self.root.withdraw()
        try:
            if modulos.get('ConsultarBitacora'):
                if hasattr(modulos['ConsultarBitacora'], 'VentanaBitacora'):
                    modulos['ConsultarBitacora'].VentanaBitacora(self.root, self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Clase VentanaBitacora no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo ConsultarBitacora no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()

    def accion_estatus_cita(self):
        self.root.withdraw()
        try:
            if modulos.get('BitacoraEsatusCita'):
                if hasattr(modulos['BitacoraEsatusCita'], 'VentanaBitacoraEstatus'):
                    modulos['BitacoraEsatusCita'].VentanaBitacoraEstatus(self.root, self.regresar_al_menu)
                else:
                    messagebox.showinfo("Info", "Clase VentanaBitacoraEstatus no encontrada")
                    self.root.deiconify()
            else:
                messagebox.showinfo("Info", "Módulo BitacoraEsatusCita no disponible")
                self.root.deiconify()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir: {e}")
            self.root.deiconify()


# Ejecución
if __name__ == "__main__":
    print("🚀 Iniciando Menú Recepcionista...")
    root = tk.Tk()
    app = MenuRecepcionista(root, 1) #50    
    root.mainloop()
from Vistas.Paciente.SolicitarCita import *
from Vistas.Paciente.ModificarDatos import *
from Vistas.Paciente.pagarCita import *
from Vistas.Paciente.CancelarCita import *
from Vistas.Paciente.HistorialCitas import *


import  os




class MenuPaciente:
    def __init__(self, root, id_usuario_loqueado):
        self.SolicitarCita = None
        self.VentanaModificarDatos = None
        self.root = root
        self.id_usuario = id_usuario_loqueado

        self.root.title("Menu de Paciente")
        self.root.geometry("700x600")
        self.root.configure(bg="#000000")

        ruta_cruz = os.path.join(
            os.path.dirname(__file__),
            "cruz.png"
        )

        self.root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
        self.root.iconphoto(False, self.root.logo_imagen)

        self.mainPrincipal = tk.Frame(self.root, bg="white", padx=40, pady=20, relief="ridge", bd=20)
        self.mainPrincipal.pack(expand=True, fill="both")

        self.titulo = tk.Label(self.mainPrincipal,
        text="Opciones disponibles",
        font= ('Arial', 20, 'bold'),
        fg= "black",
        bg="white"
            )

        self.titulo.pack(pady=(0, 30))


        self.btnModificar = tk.Button(self.mainPrincipal,
        text="Modificar Datos", font=('Arial', 20, 'bold'),
        bg="#3498DB",
        fg="white",
        relief='flat',
        width=40,
        pady=10,
        cursor='hand2',
        command=self.modificarDatos
        )
        self.btnModificar.pack(pady=5)

        self.btnSolicitarC = tk.Button(self.mainPrincipal,
        text="Solicitar cita", font=('Arial', 20, 'bold'),
        bg="#3498DB",
        fg="white",
        relief='flat',
        width=40,
        pady=10,
        cursor='hand2',
        command=self.solicitarCita
        )
        self.btnSolicitarC.pack(pady=5)

        self.btnCancelarC = tk.Button(self.mainPrincipal,
        text="Cancelar Cita", font=('Arial', 20, 'bold'),
        bg="#3498DB",
        fg="white",
        relief='flat',
        width=40,
        pady=10,
        cursor='hand2',
        command=self.cancelarCita
        )
        self.btnCancelarC.pack(pady=5)

        self.btnHistorial = tk.Button(self.mainPrincipal,
        text="Ver historial", font=('Arial', 20, 'bold'),
        bg="#3498DB",
        fg="white",
        relief='flat',
        width=40,
        pady=10,
        cursor='hand2',
        command=self.historialCitas
        )
        self.btnHistorial.pack(pady=5)

        self.btnPagar = tk.Button(self.mainPrincipal,
        text="Pagar", font=('Arial', 20, 'bold'),
        bg="#3498DB",
        fg="white",
        relief='flat',
        width=40,
        pady=10,
        cursor='hand2',
        command=self.pagarCita
                                  )
        self.btnPagar.pack(pady=5)

    def regresarMenu(self):
     self.root.deiconify()

    def solicitarCita(self):
        self.root.withdraw()
        SolicitarCitaPaciente(self.root, self.id_usuario, self.regresarMenu)

    def modificarDatos(self):
        #self.root.withdraw()
        ModificarDatos(self.root, self.id_usuario, None)

    def pagarCita(self):
        self.root.withdraw()
        PagoCitas(self.root, self.id_usuario, self.regresarMenu)

    def cancelarCita(self):
        self.root.withdraw()
        CancelarCita(self.root, self.id_usuario, self.regresarMenu)

    def historialCitas(self):
        self.root.withdraw()
        HistorialCitas(self.id_usuario, self.regresarMenu)

if __name__ == "__main__":
    root = tk.Tk()

    app = MenuPaciente(root, 53)#53
    #pruebaF@gmail.com 123456789Mtz&
    root.mainloop()

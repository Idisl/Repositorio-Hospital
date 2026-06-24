
from tkinter import *

tk = Tk()

miFrame = Frame(tk, width=800, height=800)
miFrame.pack()

miNombre=StringVar()

cuadroNombre=Entry(miFrame, textvariable=miNombre)

cuadroNombre.grid(row=0,column=1,padx=10,pady=10)
cuadroNombre.config(fg="red", justify="center")
cuadroApellido=Entry(miFrame)
cuadroApellido.grid(row=1,column=1,padx=10,pady=10)
cuadroApellido.config(fg="red", justify="center")
cuadroDireccion=Entry(miFrame)
cuadroDireccion.grid(row=2,column=1,padx=10,pady=10)
cuadroDireccion.config(fg="red", justify="center")

#ocultar tipo contraseña
cuadroPass=Entry(miFrame)
cuadroPass.grid(row=3,column=1,padx=10,pady=10)
cuadroPass.config(show="*")
cuadroComentario=Text(miFrame, width=15,height=10)
cuadroComentario.grid(row=4,column=1,padx=10,pady=10)
Scrollbar=Scrollbar(miFrame, command=cuadroComentario.yview)
Scrollbar.grid(row=4,column=2, sticky="nsew")
cuadroComentario.config(yscrollcommand=Scrollbar.set)

nombreLabel = Label(miFrame, text="Nombre: ")
nombreLabel.grid(row=0,column=0, sticky="e", padx=30, pady=5)
nombreEntry = Entry(miFrame)
apellidoLabel = Label(miFrame, text="Apellido: ")
apellidoLabel.grid(row=1,column=0, sticky="e", padx=30, pady=5)
direccionLabel = Label(miFrame, text="Direccion: ")
direccionLabel.grid(row=2,column=0, sticky="e", padx=30, pady=5)

passLabel = Label(miFrame, text="contraseña: ")
passLabel.grid(row=3,column=0, sticky="e", padx=30, pady=5)
comentarioLabel = Label(miFrame, text="Comentario: ")
comentarioLabel.grid(row=4,column=0, sticky="e", padx=10, pady=10)

def codigoBoton():
    miNombre.set("Matias")
botonEnvio=Button(tk, text="Enviar", command=codigoBoton)
botonEnvio.pack()



tk.mainloop()
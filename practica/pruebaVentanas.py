from tkinter import *

tk = Tk()

tk.title("Prueba de ventanas")
#tk.geometry("800x800")

#miframe = Frame()
#miframe.pack(fill="both", expand=True)
#miframe.config(bg="red")
#miframe.config(width="800", height="600")
#miframe.config(bd=20)
#miframe.config(relief="groove")
#miframe.config(cursor="hand2")
#miframe.pack(fill="both", expand=True)

#miFrame = Frame(tk, width=400, height=400)
#miFrame.pack()

#miLabel = Label(miFrame, text="Prueba de ventanas", fg="red").place(x=100, y=100)

miFrame = Frame(tk, width=800, height=800)
miFrame.pack()

cuadroNombre=Entry(miFrame)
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


nombreLabel = Label(miFrame, text="Nombre: ")
nombreLabel.grid(row=0,column=0, sticky="e", padx=30, pady=5)
nombreEntry = Entry(miFrame)
apellidoLabel = Label(miFrame, text="Apellido: ")
apellidoLabel.grid(row=1,column=0, sticky="e", padx=30, pady=5)
direccionLabel = Label(miFrame, text="Direccion: ")
direccionLabel.grid(row=2,column=0, sticky="e", padx=30, pady=5)

passLabel = Label(miFrame, text="contraseña: ")
passLabel.grid(row=3,column=0, sticky="e", padx=30, pady=5)



tk.mainloop()

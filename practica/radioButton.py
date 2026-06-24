from struct import pack
from tkinter import *

tk = Tk()

opcion=IntVar()

def imroimir():
    if opcion.get() == 1:
        etiqueta.config(text="Masculino elegido")
    else:
        etiqueta.config(text="Femenitno elegido")

Label(tk,text="seleccion: " ).pack()

Radiobutton(tk, text="masculino", variable=opcion, value=1, command=imroimir).pack()
Radiobutton(tk, text="femenino", variable=opcion, value=2, command=imroimir).pack()

etiqueta=Label(tk, text="etiqueta: ")
etiqueta.pack()
tk.mainloop()
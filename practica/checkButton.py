
from tkinter import *

tk = Tk()

opcionElegida=IntVar()

arroz=IntVar()
fideos=IntVar()
azucar=IntVar()

def opcionCompras():
    opcionElegida=""

    if arroz.get()==1:
        opcionElegida="Arroz"
    if fideos.get() == 1:
        opcionElegida = "Fideos"
    if azucar.get() == 1:
        opcionElegida = "Azucar"

    textoFinal.config(text=opcionElegida)

frame = Frame(tk)
frame.pack()

Label(frame,text="elige uno", width=50).pack()


Checkbutton(frame, text="Arroz", variable=arroz, onvalue=1, offvalue=0, command=opcionCompras).pack()
Checkbutton(frame, text="Azucar", variable=azucar, onvalue=1, offvalue=0, command=opcionCompras).pack()
Checkbutton(frame, text="fideo", variable=fideos, onvalue=1, offvalue=0, command=opcionCompras).pack()

textoFinal=Label(tk)
textoFinal.pack()


tk.mainloop()